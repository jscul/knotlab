# Reading several sizes after the last prescribed payment

[Question and fixed test](../plan/age.md) · [Earlier centered estimate](../../ONE-COMMON-LOSS-20261214-001/unmarked/estimates.md) · [Whole-population drift](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together) · [Ordinary size limit](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md)

Use the free drawing, first name uniformly, then its partner uniformly. At the start of observation write \(N\) for the **whole** population. After \(j\) draws it is \(N_j=N+4j\). Each name initiates at rate one in the equivalent independent part clocks. In discrete draws every legal pair in a part of size \(s\) costs \(2/[N_j(s-1)]\). Nothing is reserved for a part we hope to read.

The following extension allows an arbitrary number of initially ordinary parts. It controls every later part in the same reading even if some smaller original groups fall below the size at which the lower estimate applies. This matters for many complete replacements, where there can be more small competitors than the count being read.

## Statement

Use the same ordinary tracking as in the cited estimate. A collection of mixed groups of sizes \(3,\ldots,6\) shares only its sum with the remaining test. More precisely, its missing predicate is the product of the mixing requirements and a predicate on its sum and the exterior. The groups are simultaneously available in one part. Mark such a collection **in the proof only** in each of any number of distinct current parts. Start with stock \(\sum(s-2)X_s\ge41\) for each collection, \(X_s\) the number of size \(s\) groups. Let
\[
 (\lambda+2s)a_s=s(1+2a_{s-1}),\quad a_2=0,\quad a_6=1,\quad
 H_i=\sum_s a_s X_{i,s}(0),
 \qquad 3<\lambda<4 .
\]
This specifies the root of \(\lambda^4+30\lambda^3+272\lambda^2+288\lambda-5760=0\). Let \(d=\sum_s s v_s\) for the limiting proportions normalized by \(\sum a_s v_s=1\) in the size limit. In particular \(6\le d\le10\). Put
\[
  P_j=\prod_{h<j}(1+\lambda/N_h),\qquad
  Q_j=\prod_{h<j}(1+2\lambda/N_h).
\]
Use the wider tracking in all parts, assigning weight \(V=\sum_s a_s X_s+m/4\) to the groups tracked there and the \(m\) further names. Initialize it with the chosen ordinary groups and any compatible groups, or just the ordinary groups and all other names untracked. Let
\(R=\sum V(0)^2-\sum H_i^2\).
This is nonnegative. In particular a pure marked part costs zero in \(R\), a marked part with \(u\) other names costs at most \(uH_i/2+u^2/16\), and an unmarked part of size \(s\) costs at most \(s^2/16\).

For \(x\ge 32\), except on a set of probability at most
\[
                         (R+C N)/x^2,                                      \tag{1}
\]
there is a matching of the initial weights \(H_i\) with the current part sizes divided by \(dP_j\), allowing zeros on either side, at **every sufficiently late rank**. The maximum error is at most \(3x\). Each \(H_i>2x\) retains its own separate continuing part and has eventual error at most \(2x\). Absolute constants are independent of the initial size, the number of marked parts, the starting history and all later time. The known weights and bands can be specified before the free draws. The observation uses part sizes alone, with no matching given to the reader. For example, counts above thresholds more than \(3x\) from zero and from every \(H_i\) are correct eventually, simultaneously. At finite ranks the normalized size may still be approaching its limiting conversion factor.

## Proof with exits

Write \(A_i\) for the narrower tracked weight and call \(i\) active until the first step its stock drops below 32. As in the earlier centered estimate the wider tracking includes each active narrower collection through the crossing step, \(s/10\le V\le s/4\) in a part of size \(s\), and the conditional changes satisfy
\[
 E_j\Delta F\le 2\lambda F/N_j+C_0,\qquad
 E_j\Delta A_i\ge(\lambda A_i-C_1)/N_j,\qquad F=\sum V^2.
\]
The first inequality includes all new parts. The second uses the actual part's service probability. Both refer to the original law even when the currently watched part gets few turns.

At each step maintain
\[
 D_j=F_j/Q_j+\sum_{i\ {\rm active}}(H_i^2-2H_i A_{i,j}/P_j).
\]
As \(P_j^2\ge Q_j\), the sum dominates the squared errors in \(A_i/P_j\) for active parts plus all squared \(V/P_j\) for unmarked parts, including descendants left behind. When \(i\) expires, **remove** its last correction term. This increases \(D\) by at most \(64H_i\), since at exit \(A_i\le\sum (s-2)X_{i,s}<32\). The total future allowance \(64\sum_{\rm active}H_i\) pays those increases once each. Before each removal the conditional drift of \(D\) is at most
\[
 C_0/Q_{j+1}+ 2C_1\sum_i H_i/(N_j P_{j+1}).
\]
Add the remaining sum of these deterministic allowances. The resulting process is nonnegative with nonpositive conditional drift. Its initial value is at most \(R+CN\) because \(\sum_iH_i\le N/4\), \(\sum1/Q_{j+1}=O(N)\) by \(2\lambda/4>1\), and \(\sum1/(N_jP_{j+1})=1/\lambda\). Stop on reaching \(x^2\) or a finite horizon and then let the horizon increase. This proves the bound on the exceptional set.

Outside it, any \(H_i>2x\) cannot expire. At exit its one continuing stock would have \(V/P_j<x\) after dropping the correction, but this alone need not contradict its earlier value. Instead, **just before** exit \(A_i/P_j>H_i-x>x\), and the change of \(A_i\) on one draw has magnitude at most one. Thus \(A_i>32\) still holds at exit for \(H_i\ge2x+1\). For \(2x<H_i<2x+1\) use the same one-step estimate: just before exit \(A_i>32\), so just after it \(A_i>31\), whereas stock at exit is an integer at most 31 and dominates \(A_i\). This proves the assertion over the whole range. An expired weight can be matched with zero. Every unmarked part has size at most \(10xP_j\), hence normalized size at most \(10x/d\). Each surviving marked part satisfies \(s_i/A_i\to d\) almost surely by the ordinary size limit. There are finitely many initial collections and the normalized \(A_i\)'s stay bounded. This proves the stated error simultaneously. Sorting loses no information for this reading, since counts above a fixed gap follow directly from any such matching.

Finally every original name eventually pays almost surely. Its first-name chance alone is \(1/N_j\) until use, and \(\sum 1/N_j\) diverges. The readout is therefore available on wholly fresh names and remains so through any number of later retirements. This last conclusion concerns a property of the sizes. It does not make the payment causing a later separation the cause of any third separation.
