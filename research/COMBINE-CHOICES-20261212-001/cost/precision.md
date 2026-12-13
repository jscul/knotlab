# Two requests hidden from the entire single-offer table

**Theorem.** Supply every exact individual permission and both whole named tables of rounded exchange loss \(d\) and disagreement \(u\), using nearest binary rounding with ties up. At each fixed precision two matched, disjoint requests can still have different joint permissions on reachable inputs. On the family below the first distinguishing number of fractional bits is \(\log_3(9/4)\log_2 N+O(\sqrt{\log N})\), where \(N\) is the number of available names. The permissions of the two requests individually agree, as do all the other individual permissions. The matching is fixed throughout.

## A named comparison from one released six

Use the six opening births yielding an independent mixed-even six and 26 other available names. Perform three doubles on that six, giving \(A,B,C\), and three on each of those, giving nine sixes \(A_1,A_2,A_3,B_1,\ldots,C_3\). Compare the identity with the permutation interchanging \(B_2,C_1\) slot by slot. Equivalently use two labelled copies of this reachable stage with that single comparison of names. The two histories are isomorphic. This comparison tests what an input permits a predictor to distinguish. Its earlier preparations involve no competing historical decisions. [Physical opening](../../WHICH-CHOICE-20261212-001/combination/replay.py) · [Three-double operation](../../WHICH-CHOICE-20261212-001/renewal/proof.md)

On the nine sixes and all their descendants perform \(n\ge0\) generations of three doubles per current six. Match every child by the same two parent slots and every individual output by its slot. There are \(N=26+54\cdot3^n\) available names. Leave the opening spares untouched in both copies. Mark one present descendant in each of the indicated old sixes, using the first child and then the first terminal slot throughout. The named requests in the first copy are \(A_1\) to \(B_1\) and \(A_2\) to \(B_2\). In the second, they are \(A_1\) to \(B_1\) and \(A_2\) to \(C_1\).

A parent is odd exactly when its three child parities have even total. The children cannot all be odd. In particular exactly one of \(A,B,C\) is odd. For the first copy hold \(C\) even and keep the third child of each of \(A,B\) even. Permit the other child parities of \(A,B\) to vary, starting with the parent parities opposite. Both requests toggle those two parent parities together, so all four settings survive at the top. The fixed even third children permit every setting at the two lower sites. At each further marked descent, fixing its two siblings even allows the same marked letter to toggle the old root parity in both directions. At the terminal six choose its other five letters mixed. These choices give a single exterior for all four settings and allow both orders of payment. In the second copy, the two independent toggles on \(A,B\) and \(A,C\) run over all four triples with odd total, including the forbidden all-odd triple. No exterior can work. Each request still works individually, since its untouched top group can be even.

In fact the acting part is one complete menu throughout. For a pair of marks in different terminal groups, freeze the parity at their first common group. At either parity there are two allowed child settings exchanged by flipping the marked child parities simultaneously, with the same third child. Lift the two individual flips below this group as above. In a single terminal group an opposite pair can flip within its prescribed mixed slice. Every root of this comparison is in that same part. Other parts are independent and untouched. Therefore the permutation preserves the entire single-offer table, including every comparison with a spare. [Threshold on the full missing relation](../../READ-THE-NEXT-SIX-20261212-001/exchange/threshold.md)

## Exactly which measurements can differ

Give each distinct missing word weight one. All nine old sixes have identical marginal distributions by permuting siblings at either level. The marked permutation preserves all measurements within an old six's descendants, at every age. Across old sixes we have \(u=1/2,\ d=(1-h)/2\), where \(h\) is the probability of remaining missing after flipping both letters. Complementing either terminal six exchanges equal and unequal marked bits while preserving flip survival. Only two values can be exchanged by the permutation. Call them \(h_s\) for marks under the same one of \(A,B,C\), and \(h_f\) for marks under different ones.

At height \(n\) let \(E_n,O_n,F_n\) be the even mass, odd mass, and the mass in either sector surviving one marked flip into the other. Write \(z_n=O_n/E_n,\ f_n=F_n/E_n\). Counting the three-child sectors gives

\[
 z_0=16/15,\quad f_0=1,\qquad
 z_{n+1}=z_n+1/(3z_n),\qquad f_{n+1}=f_n(2+1/z_n)/3 .
\]

When two different children are marked, their ancestor's conditional two-flip survival at even parity is \(2f_n^2/(3z_n)\). At odd parity multiply this by \((1+z_n)/z_{n+1}\). Indeed the even sector requires the third child even and the two marked parities opposite. The odd sector permits either third-child parity with two orientations. An ancestor in \(A,B,C\) is odd with probability exactly \(1/3\), and the original released root is certainly even. Hence

\[
 h_s=\frac{2f_n^2}{3z_n}
       \frac{2+(1+z_n)/z_{n+1}}{3},
 \qquad h_f=\frac{2f_{n+1}^2}{3z_{n+1}} .
\]

Both values occur on matched entries that change, for instance \(B_1,B_2\) compared with \(B_1,C_1\). Both are positive, \(h_f<h_s\), and \(h_f/h_s\to4/9\). These follow from \(z_{n+1}>z_n>1\), \(1+z_n>z_{n+1}\) and \(z_n\to\infty\). All pairs touching a spare have the same measurements in both copies. [Filling and flip counts](../../WHICH-CHOICE-20261212-001/aging/proof.md) · [Conditional two-flip counts](../../WHICH-CHOICE-20261212-001/aging/rounding.md#measurements-at-bounded-and-growing-heights)

At zero fractional bits, every changing \(d\) rounds to zero because both are strictly below half. At any positive number \(b\) of fractional bits, \(h_s<2^{-b}\) puts both values of \(d\) in the interval rounding to \(1/2\). Conversely \(2^{-b}<(h_s-h_f)/2\) makes their gap greater than the spacing, so the two rounded entries differ under any tie convention. Since their limiting ratio is strictly less than one, the smallest separating \(b\) is

\[
 b_*(n)=\log_2(1/h_s)+O(1)
        =\log_2(z_n/f_n^2)+O(1).
\]

This argument needs no monotonicity of equality under successive nearest rounding.

For the finer growth estimate, squaring the recurrence gives
\(z_i^2=2i/3+O(\log(i+2))\), since \(z_{i+1}^2-z_i^2=2/3+1/(9z_i^2)\).
Consequently \(\sum_{i<n}1/z_i=\sqrt{6n}+O(1)\) and
\(\sum_{i<n}1/z_i^2=(3/2)\ln n+O(1)\). The errors after replacing \(z_i^2\) by \(2i/3\) are summable for \(i\ge1\). Expanding \(\ln(1+1/(2z_i))\) through its quadratic term also leaves a summable error. Substitution in the product for \(f_n\) yields

\[
 b_*(n)=n\log_2(9/4)-\frac{\sqrt{6n}}{\ln2}
          +\tfrac78\log_2 n+O(1).
\]

Thus the bound on this named comparison is sharp to a bounded additive number of bits. It is a precision cost for an input representation. A reader told the hierarchy and the two named requests can give the answer by checking which top children those requests join.
